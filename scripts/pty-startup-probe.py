#!/usr/bin/env python3
"""Time an interactive CLI/TUI from spawn to first prompt, over a pty (POSIX).

Why a pty: interactive CLIs (prompt_toolkit, rich, readline, curses) render differently on a
non-tty and some refuse to start, so `subprocess.run(..., capture_output=True)` measures the
wrong thing or hangs. A pty is the only faithful instrument for time-to-prompt.

Usage:
    python3 pty-startup-probe.py --cmd "hermes --cli" --runs 5
    python3 pty-startup-probe.py --cmd "mytool --profile x" --runs 10 \
        --prompt-regex '^\\$ ' --quit "/quit"

Prints one line per run (seconds to prompt), then n/median/min/max and a spread warning.

Do NOT add a thread join, a settle-sleep or a warm-up inside the probe: whatever you wait for
contributes to the number you report. The probe bounds itself with --deadline, reads the pty to
EOF, and reaps the child.
"""
from __future__ import annotations

import argparse
import os
import pty
import re
import select
import statistics
import sys
import time

# Common prompt glyphs across prompt_toolkit / rich / ipython / plain readline.
DEFAULT_PROMPTS = ("\u276f", "\u203a", ">>> ", "$ ")
GRACE_AFTER_QUIT_S = 10.0
ANSI_RE = re.compile(rb"\x1b\[[0-9;?]*[a-zA-Z]")


def run_once(cmd, prompt_re, quit_text, deadline, env_extra):
    t0 = time.perf_counter()
    pid, fd = pty.fork()
    if pid == 0:  # child
        os.environ.setdefault("TERM", "xterm-256color")
        for key, value in (env_extra or {}).items():
            os.environ[key] = value
        try:
            os.execvp(cmd[0], cmd)
        except OSError:
            os._exit(127)

    buf = b""
    prompt_at = None
    quit_at = None
    try:
        while True:
            elapsed = time.perf_counter() - t0
            if elapsed > deadline:
                break
            if quit_at is not None and elapsed - quit_at > GRACE_AFTER_QUIT_S:
                break
            ready, _, _ = select.select([fd], [], [], 0.05)
            if not ready:
                continue
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                break
            if not chunk:
                break
            buf += chunk
            if prompt_at is None and prompt_re.search(
                ANSI_RE.sub(b"", buf).decode("utf-8", "replace")
            ):
                prompt_at = time.perf_counter() - t0
                if quit_text:
                    try:
                        os.write(fd, (quit_text + "\r").encode())
                        quit_at = time.perf_counter() - t0
                    except OSError:
                        break
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
        # Reap a child that never took the quit, so runs do not accumulate orphans.
        try:
            os.kill(pid, 9)
        except OSError:
            pass
        try:
            os.waitpid(pid, 0)
        except OSError:
            pass
    return prompt_at, buf.decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser(description="Measure time-to-first-prompt over a pty.")
    ap.add_argument("--cmd", required=True, help="command line (split on spaces, no shell)")
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--deadline", type=float, default=120.0, help="wall seconds per run")
    ap.add_argument("--prompt-regex", default=None,
                    help="regex marking the first prompt (default: common glyphs)")
    ap.add_argument("--quit", default="/exit",
                    help="text sent once the prompt appears; empty string never quits")
    ap.add_argument("--env", action="append", default=[], metavar="K=V")
    ap.add_argument("--show-tail", action="store_true", help="dump the pty tail on a miss")
    args = ap.parse_args()

    prompt_re = re.compile(
        args.prompt_regex if args.prompt_regex
        else "|".join(re.escape(g) for g in DEFAULT_PROMPTS)
    )
    env_extra = dict(kv.split("=", 1) for kv in args.env)
    cmd = args.cmd.split()

    times = []
    for i in range(args.runs):
        prompt_at, tail = run_once(cmd, prompt_re, args.quit or None,
                                   args.deadline, env_extra)
        if prompt_at is None:
            print("run %d: NO PROMPT within %.0fs — is --prompt-regex right?"
                  % (i + 1, args.deadline))
            if args.show_tail:
                print(tail[-2000:])
            continue
        times.append(prompt_at)
        print("run %d: %.3f s" % (i + 1, prompt_at))

    if not times:
        return 1
    spread = max(times) - min(times)
    print("n=%d  median=%.3f  min=%.3f  max=%.3f  spread=%.3f"
          % (len(times), statistics.median(times), min(times), max(times), spread))
    if len(times) > 1 and spread > 0.25 * statistics.median(times):
        print("WARNING: spread is large vs the median — raise --runs, unload the machine,\n"
              "         and do not claim an improvement smaller than the spread.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
