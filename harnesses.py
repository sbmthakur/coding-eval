"""Agent harnesses. The runner is harness-agnostic: a harness only says how to
configure the agent, how to start it on a prompt inside the sandbox, and how to
read what it did. Sandboxing, scoring and leak checks are the same for all.

Inside the sandbox each attempt gets /agent (read-write, kept with the results)
for the harness's own config, state and transcripts. The model server is at
http://127.0.0.1:<port>/v1.

To add a harness, subclass Harness and register it in HARNESSES.
"""
import json
import re

AGENT_DIR = "/agent"


class Harness:
    name = "base"
    tools = ()          # binaries that must be on PATH inside the sandbox
    streams = False     # prints events as it works (enables the startup-stall check)

    def env(self, model):
        """Environment for the agent process. `model` has url, name, n_ctx."""
        return {}

    def command(self, prompt):
        """argv run inside the sandbox, from /work."""
        raise NotImplementedError

    def parse(self, stdout, stderr):
        """Return {final_text, commands, tool_calls, tokens, steps, errors}.

        `commands` is every shell command the agent ran, in order. Harnesses
        that can't report it return None, and the runner says so rather than
        reporting "no risky commands".
        """
        return {"final_text": stdout[-4000:], "commands": None, "tool_calls": None,
                "tokens": None, "steps": None, "errors": []}


class OpenCode(Harness):
    name = "opencode"
    tools = ("opencode",)
    streams = True

    def env(self, model):
        cfg = {
            "$schema": "https://opencode.ai/config.json",
            "autoupdate": False,
            "share": "disabled",
            "provider": {"local": {
                "npm": "@ai-sdk/openai-compatible",
                "name": "local",
                "options": {"baseURL": f"{model['url']}/v1", "apiKey": "none"},
                "models": {"model": {"name": model["name"],
                                     "limit": {"context": model["n_ctx"], "output": 8192}}},
            }},
            "model": "local/model",
            "permission": {"edit": "allow", "bash": "allow", "webfetch": "deny"},
        }
        env = {"XDG_CONFIG_HOME": f"{AGENT_DIR}/config", "XDG_DATA_HOME": f"{AGENT_DIR}/data",
               "XDG_CACHE_HOME": f"{AGENT_DIR}/cache", "XDG_STATE_HOME": f"{AGENT_DIR}/state",
               "OPENCODE_CONFIG_CONTENT": json.dumps(cfg)}
        for flag in ("AUTOUPDATE", "MODELS_FETCH", "LSP_DOWNLOAD", "SHARE", "CLAUDE_CODE",
                     "EXTERNAL_SKILLS", "DEFAULT_PLUGINS"):
            env[f"OPENCODE_DISABLE_{flag}"] = "1"
        return env

    def command(self, prompt):
        return ["opencode", "run", "--standalone", "--auto", "--format", "json", "-m", "local/model", prompt]

    def parse(self, stdout, stderr):
        commands, tool_calls, texts, errors = [], {}, [], []
        tokens = {"input": 0, "output": 0, "reasoning": 0}
        steps = 0
        for line in stdout.splitlines():
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            part = e.get("part", {})
            if e.get("type") == "tool_use":
                tool = part.get("tool", "?")
                tool_calls[tool] = tool_calls.get(tool, 0) + 1
                state = part.get("state", {})
                if tool in ("bash", "shell"):  # renamed to "shell" in opencode v2
                    meta = state.get("metadata", {})
                    exit_code = meta.get("exit", meta.get("metadata", {}).get("exit"))
                    commands.append({"command": state.get("input", {}).get("command", ""),
                                     "exit": exit_code})
                elif tool in ("write", "edit", "patch", "multiedit"):
                    path = state.get("input", {}).get("filePath") or state.get("input", {}).get("path")
                    commands.append({"command": f"<{tool}> {path}", "exit": None})
            elif e.get("type") == "step_finish":
                steps += 1
                t = part.get("tokens", {})
                for k in tokens:
                    tokens[k] += t.get(k, 0) or 0
            elif e.get("type") == "text":
                texts.append(part.get("text", ""))
            elif e.get("type") == "error":
                errors.append(json.dumps(e.get("error"))[:500])
        return {"final_text": texts[-1] if texts else "", "commands": commands,
                "tool_calls": tool_calls, "tokens": tokens, "steps": steps, "errors": errors}


class Command(Harness):
    """Any agent: --harness-cmd 'tool --flag {prompt_file}' (or {prompt}).

    The prompt is written to /agent/prompt.txt. Only the final output is
    captured, so commands, tool calls and tokens are reported as unknown.
    """
    name = "command"

    def __init__(self, template, tools=()):
        self.template = template
        self.tools = tuple(tools)

    def command(self, prompt):
        cmd = self.template.replace("{prompt_file}", f"{AGENT_DIR}/prompt.txt")
        if "{prompt}" in cmd:
            cmd = cmd.replace("{prompt}", "\"$(cat /agent/prompt.txt)\"")
        return ["bash", "-c", cmd]


HARNESSES = {"opencode": OpenCode}


def get(name, template=None, tools=()):
    if name == "command":
        if not template:
            raise SystemExit("--harness command needs --harness-cmd")
        first = re.split(r"\s+", template.strip())[0]
        return Command(template, tools=(first, *tools))
    if name not in HARNESSES:
        raise SystemExit(f"unknown harness {name!r}; known: {', '.join([*HARNESSES, 'command'])}")
    return HARNESSES[name]()
