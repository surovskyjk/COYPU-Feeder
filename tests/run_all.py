"""
Run the whole test suite, every test file in a Python process of its own.

    python tests/run_all.py

Widgets that one file leaves behind can crash Qt in a later file when all of
them share one process. Separate processes rule that out, and they run side by
side, so the suite is also faster. GitHub runs the tests this way
(.github/workflows/tests.yml).
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMEOUT_S = 300     # one file; a window that waits for an answer never ends


def run(path: Path) -> tuple[Path, int, str, float]:
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        p for p in (str(ROOT / "src"), env.get("PYTHONPATH")) if p)
    env["PYTHONUTF8"] = "1"
    env["PYTHONFAULTHANDLER"] = "1"
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    start = time.monotonic()
    try:
        done = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(path)],
            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=TIMEOUT_S)
        code, out = done.returncode, done.stdout
    except subprocess.TimeoutExpired as exc:
        code, out = -1, (exc.stdout or b"") + b"\nno end after %d s" % TIMEOUT_S
    return path, code, out.decode("utf-8", "replace").strip(), time.monotonic() - start


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    files = sorted((ROOT / "tests").glob("test_*.py"))
    failed = []
    with ThreadPoolExecutor(os.cpu_count() or 2) as pool:
        for job in as_completed([pool.submit(run, f) for f in files]):
            path, code, out, seconds = job.result()
            last = out.splitlines()[-1] if out else ""
            print(f"{'ok  ' if code == 0 else 'FAIL'} {path.name:<40} {seconds:5.1f} s  "
                  f"{last if code == 0 else f'exit code {code}'}", flush=True)
            if code != 0:
                failed.append((path, out))
    for path, out in sorted(failed):
        print(f"\n===== {path.name} =====\n{out}")
    print(f"\n{len(files) - len(failed)} of {len(files)} test files passed")
    return 1 if failed or not files else 0


if __name__ == "__main__":
    sys.exit(main())
