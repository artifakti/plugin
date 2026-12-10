#!/usr/bin/env python3
"""One check round: build, self-test, screenshots. Prints a short summary only.

Usage: python3 -I check.py <work-folder> [--no-shots] [--reset-limit]

Allows 3 runs per page (the first check + 2 fix rounds), counted in <W>/.check-runs.
A 4th run prints LIMIT and exits 3 without running. --reset-limit starts the count again: use it only when the
user asks for more work on the page (an update request), never to get past the limit in one build.

Runs build.py (<W>/src -> <W>/index.html), then try.py on the page, then shot.py into <W>/shots.
Prints every ERROR / WARN / JSERR / FLAG line, the Try steps and the slider sweeps (cut to 200 characters),
and the screenshot files. Exit 1 if the build fails, a JS error shows, or the self-test flags something.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(script, *args):
    p = subprocess.run([sys.executable, "-I", str(HERE / script), *map(str, args)], capture_output=True, text=True, timeout=600)
    # Chrome's own "The browser is shutting down" line is noise, not a page fault
    return p.returncode, [ln for ln in (p.stdout + p.stderr).splitlines() if "browser is shutting down" not in ln]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    w = Path(args[0]).expanduser().resolve()
    page = w / "index.html"
    bad = 0
    # run limit: the skill allows the first check + 2 fix rounds; more rounds cost tokens for little gain (test 2 logs)
    counter = w / ".check-runs"
    if "--reset-limit" in sys.argv and counter.exists():
        counter.unlink()
    runs = int(counter.read_text()) if counter.exists() else 0
    if runs >= 3:
        print("LIMIT  3 check runs done (first check + 2 fix rounds). Stop fixing. Report the open WARN/FLAG lines and what you could not fix.")
        sys.exit(3)
    counter.write_text(str(runs + 1))
    print(f"RUN    {runs + 1} of 3")

    print("== build")
    rc, lines = run("build.py", w / "src", page)
    for ln in lines:
        if ln.startswith(("ERROR", "WARN", "OK")):
            print(ln)
    if rc:
        print("STOP   the build failed; fix the ERROR lines first")
        sys.exit(1)

    print("\n== self-test (try.py)")
    rc, lines = run("try.py", page)
    bad |= rc
    for ln in lines:
        if ln.strip():
            print(ln if len(ln) <= 200 else ln[:197] + "...")

    if "--no-shots" not in sys.argv:
        print("\n== screenshots (shot.py)")
        rc, lines = run("shot.py", page, w / "shots")
        bad |= rc
        shots = [ln.split(None, 1)[1] for ln in lines if ln.startswith("SHOT")]
        for ln in lines:
            if not ln.startswith("SHOT") and ln.strip():
                print(ln[:300])
        print(f"SHOTS  {len(shots)} files in {w / 'shots'}: " + ", ".join(Path(s).name for s in shots))

    print(f"\n{'FAIL' if bad else 'DONE'}   check round finished")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
