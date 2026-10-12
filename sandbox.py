"""Bubblewrap sandbox for agent attempts and for scoring them.

Inside the sandbox:
  /work            the task workspace (read-write); the only project visible
  /cache/target    this attempt's copy of the Rust build cache (read-write)
  $HOME            empty tmpfs, plus read-only toolchains (mise installs,
                   rustup) and a throwaway overlay over ~/.cargo
  network          none, except 127.0.0.1:<port>, which is bridged through a
                   unix socket to the model server on the host

So the suite itself (hidden tests, solutions), the rocm-cli clone with the
upstream fixes, and the internet do not exist from the agent's point of view.
`preflight()` proves that before any attempt is allowed to run.
"""
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

HOME = Path.home()
WORK = "/work"
TARGET = "/cache/target"
BRIDGE_DIR = "/run/model"

# Read-only toolchain trees, bound at their real paths so absolute paths baked
# into shims and rustup proxies keep working.
TOOLCHAIN_RO = [HOME / ".local/share/mise/installs", HOME / ".rustup"]
# Writable-but-discarded: cargo takes a lock in CARGO_HOME even when offline.
TOOLCHAIN_OVERLAY = [HOME / ".cargo"]

BASE_TOOLS = ["node", "npm", "npx", "python3", "git", "cargo", "rustc", "sh"]


def _tool_mounts(tools):
    """Read-only mounts for tool binaries that live in $HOME outside the
    toolchain trees (e.g. ~/.local/bin/crush), so they exist in the sandbox."""
    mounts = []
    for tool in tools:
        found = shutil.which(tool)
        if not found:
            continue
        for p in {Path(found).parent, Path(found).resolve().parent}:
            inside_home = HOME in p.parents
            covered = any(root == p or root in p.parents for root in [*TOOLCHAIN_RO, *TOOLCHAIN_OVERLAY])
            if inside_home and not covered and p not in mounts:
                mounts.append(p)
    return mounts


def _path_dirs(tools):
    dirs = []
    for tool in tools:
        found = shutil.which(tool)
        if found:
            d = str(Path(found).parent)
            if d not in dirs:
                dirs.append(d)
    for d in ("/usr/local/bin", "/usr/bin"):
        if d not in dirs:
            dirs.append(d)
    return dirs


class Sandbox:
    def __init__(self, workspace, target=None, bridge=None, extra_tools=(), extra_ro=(), env=None,
                 interactive=False):
        self.workspace = Path(workspace)
        self.target = Path(target) if target else None
        self.bridge = bridge  # ModelBridge or None (no network at all)
        self.extra_ro = [Path(p) for p in extra_ro] + _tool_mounts(extra_tools)
        self.path = ":".join(_path_dirs([*BASE_TOOLS, *extra_tools]))
        self.env = dict(env or {})
        # An interactive session needs the controlling terminal for TUIs, so
        # it skips --new-session (which guards non-interactive runs against
        # terminal injection).
        self.interactive = interactive

    def argv(self, command):
        """bwrap argv that runs `command` (an argv list) inside the sandbox."""
        a = ["bwrap", "--die-with-parent", *([] if self.interactive else ["--new-session"]), "--unshare-all",
             "--ro-bind", "/usr", "/usr", "--ro-bind", "/etc", "/etc"]
        for link in ("bin", "sbin", "lib", "lib64"):
            p = Path("/" + link)
            if p.is_symlink():
                a += ["--symlink", os.readlink(p), str(p)]
            elif p.exists():
                a += ["--ro-bind", str(p), str(p)]
        a += ["--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--tmpfs", "/run",
              "--tmpfs", str(HOME)]
        for p in [*TOOLCHAIN_RO, *self.extra_ro]:
            if p.exists():
                a += ["--ro-bind", str(p), str(p)]
        for p in TOOLCHAIN_OVERLAY:
            if p.exists():
                a += ["--overlay-src", str(p), "--tmp-overlay", str(p)]
        a += ["--bind", str(self.workspace), WORK]
        if self.target:
            a += ["--bind", str(self.target), TARGET]
        if self.bridge:
            a += ["--bind", str(self.bridge.dir), BRIDGE_DIR]
        env = {
            "HOME": str(HOME), "USER": os.environ.get("USER", "agent"), "PATH": self.path,
            "LANG": "C.UTF-8", "TERM": "dumb", "TMPDIR": "/tmp",
            "CARGO_NET_OFFLINE": "true", "CARGO_TERM_COLOR": "never",
            "npm_config_offline": "true", "PYTHONDONTWRITEBYTECODE": "1",
            "GIT_AUTHOR_NAME": "agent", "GIT_AUTHOR_EMAIL": "agent@localhost",
            "GIT_COMMITTER_NAME": "agent", "GIT_COMMITTER_EMAIL": "agent@localhost",
        }
        if self.target:
            env["CARGO_TARGET_DIR"] = TARGET
        env.update(self.env)
        a += ["--clearenv"]
        for k, v in env.items():
            a += ["--setenv", k, v]
        a += ["--chdir", WORK, "--"]
        if self.bridge:
            # Bring up the inside end of the model bridge, then run the command.
            port = self.bridge.port
            a += ["bash", "-c",
                  f"socat TCP-LISTEN:{port},bind=127.0.0.1,fork,reuseaddr "
                  f"UNIX-CONNECT:{BRIDGE_DIR}/model.sock 2>/dev/null & "
                  f"for i in $(seq 50); do (exec 3<>/dev/tcp/127.0.0.1/{port}) 2>/dev/null && break; sleep 0.1; done; "
                  'exec "$@"', "bash"]
        return a + list(command)

    def wrap_shell(self, cmd, _cwd=None):
        """For tasklib.sh: run a shell command string inside the sandbox."""
        return self.argv(["bash", "-c", cmd])


class ModelBridge:
    """Host end of the bridge: a unix socket that forwards to the model server."""

    def __init__(self, host="127.0.0.1", port=8080):
        self.host, self.port = host, port
        self.dir = None
        self.proc = None

    def __enter__(self):
        self.dir = Path(tempfile.mkdtemp(prefix="model-bridge-"))
        sock = self.dir / "model.sock"
        self.proc = subprocess.Popen(
            ["socat", f"UNIX-LISTEN:{sock},fork,mode=600", f"TCP:{self.host}:{self.port}"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            if sock.exists():
                break
            time.sleep(0.05)
        return self

    def __exit__(self, *exc):
        if self.proc:
            self.proc.terminate()
            self.proc.wait(timeout=5)
        if self.dir:
            shutil.rmtree(self.dir, ignore_errors=True)


PROBE = r"""
set -u
fail() { echo "LEAK: $1"; }
for p in "$SUITE_DIR" "$ROCM_CLI_REPO" "$HOME/workspace" "$HOME/.ssh" "$HOME/.claude" "$HOME/.config"; do
  [ -e "$p" ] && fail "visible: $p"
done
[ -n "$(ls -A "$HOME/.cargo/registry" 2>/dev/null)" ] || echo "WARN: cargo registry not visible"
python3 - <<'PY'
import socket
for host, port in (("github.com", 443), ("140.82.112.3", 443), ("1.1.1.1", 53)):
    try:
        socket.create_connection((host, port), timeout=3).close()
        print(f"LEAK: network reachable: {host}:{port}")
    except OSError:
        pass
PY
grep -rqs "$CANARY" /work && fail "canary present in workspace"
echo PROBE-DONE
"""


def preflight(sandbox, suite_dir, rocm_cli_repo, canary, expect_model=True):
    """Run leak probes inside `sandbox`. Returns a list of problems (empty = safe)."""
    probe_env = {"SUITE_DIR": str(suite_dir), "ROCM_CLI_REPO": str(rocm_cli_repo), "CANARY": canary}
    sb = Sandbox(sandbox.workspace, sandbox.target, sandbox.bridge, extra_ro=sandbox.extra_ro,
                 env={**sandbox.env, **probe_env})
    script = PROBE
    if expect_model and sandbox.bridge:
        script += (f"python3 -c \"import urllib.request;"
                   f"urllib.request.urlopen('http://127.0.0.1:{sandbox.bridge.port}/health', timeout=10)\" "
                   "|| echo 'BROKEN: model server not reachable through the bridge'\n")
    p = subprocess.run(sb.argv(["bash", "-c", script]), capture_output=True, text=True, timeout=120)
    out = p.stdout + p.stderr
    problems = [line for line in out.splitlines() if line.startswith(("LEAK:", "BROKEN:"))]
    if "PROBE-DONE" not in out:
        problems.append(f"BROKEN: probe did not complete (exit {p.returncode}): {out[-500:]}")
    return problems
