"""
Self-test for evals/check_production.sh (BACKLOG 2026-12-03), run against a fake
server on 127.0.0.1, plus one live case against production.

The defect it pins: `curl -s URL | grep -c PHRASE` reports a failed fetch as
"phrase absent". The script must exit 2 (fetch failed, content not judged) for a
cut-off body, an HTTP error, a stall and a refused connection, and keep exit 1
for genuinely wrong content (stale generated_at, missing phrase).

Break-then-confirm: three mutants of the script, each with one protection
removed, must each break at least one case. A mutant that breaks nothing means
this test cannot see that protection.

No side effects: nothing in the repo is written. Mutants run from a temp dir.

Run:  .venv/bin/python evals/test_check_production.py
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "evals/check_production.sh"
APPID = "1533390"
PHRASE = "very young players using racial slurs"
LOCAL = json.loads((REPO / "site/public/verdicts" / (APPID + ".json")).read_text())
JSON_OK = json.dumps(LOCAL).encode()
JSON_STALE = json.dumps(dict(LOCAL, generated_at="2026-08-13T09:55:42Z")).encode()
# the phrase sits past byte 17,000, as on the real page (first at byte 17,972)
PAGE_OK = (b"<html>" + b"x" * 17000 + PHRASE.encode() + b"y" * 30000 + b"</html>")
PAGE_ABSENT = PAGE_OK.replace(PHRASE.encode(), b"z" * len(PHRASE))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, length=None):
        self.send_response(code)
        self.send_header("Content-Length", str(len(body) if length is None else length))
        self.send_header("ETag", '"fake-%s"' % code)
        self.end_headers()
        self.wfile.write(body)
        self.wfile.flush()

    def do_GET(self):
        _, mode, *rest = self.path.split("/")
        is_json = rest[0] == "verdicts"
        if is_json:
            return self.send(200, JSON_STALE if mode == "stale" else JSON_OK)
        if mode in ("ok", "stale"):
            return self.send(200, PAGE_OK)
        if mode == "absent":
            return self.send(200, PAGE_ABSENT)
        if mode == "truncated":  # promise the full page, send 10 KB, hang up
            self.send(200, PAGE_OK[:10000], length=len(PAGE_OK))
            self.close_connection = True
            return
        if mode == "http500":
            return self.send(500, b"<html>error</html>")
        if mode == "stall":  # accept, say nothing for 8 s, hang up
            time.sleep(8)
            self.close_connection = True
            return


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def run(script, base, phrase=PHRASE, timeout="2"):
    env = dict(os.environ, WORTHIT_BASE=base, CHECK_TIMEOUT=timeout)
    t0 = time.time()
    p = subprocess.run(["bash", str(script), APPID, phrase], env=env,
                       capture_output=True, text=True, timeout=60)
    return p.returncode, time.time() - t0, p.stdout + p.stderr


def old_check(base):
    """The check this replaces, verbatim in shape: curl -s | grep -c."""
    p = subprocess.run("curl -s -m 10 '%s/verdict/%s' | grep -cF '%s'" % (base, APPID, PHRASE),
                       shell=True, capture_output=True, text=True, timeout=60)
    return p.stdout.strip()


def main():
    port = free_port()
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    fake = "http://127.0.0.1:%d" % port
    refused = "http://127.0.0.1:%d" % free_port()  # nothing listens here

    # name, base, phrase, expected exit, max seconds, old check would say
    cases = [
        ("ok",        fake + "/ok",        PHRASE, 0, None),
        ("absent",    fake + "/absent",    PHRASE, 1, None),
        ("stale",     fake + "/stale",     PHRASE, 1, None),
        ("truncated", fake + "/truncated", PHRASE, 2, None),
        ("http500",   fake + "/http500",   PHRASE, 2, None),
        ("stall",     fake + "/stall",     PHRASE, 2, 5.0),
        ("refused",   refused,             PHRASE, 2, None),
    ]

    def suite(script, verbose):
        broken, ran = [], 0
        for name, base, phrase, want, max_s in cases:
            rc, secs, out = run(script, base, phrase)
            if "RESULT:" not in out:
                print("  %-10s SUITE DID NOT RUN (no RESULT line): %s" % (name, out[-200:]))
                return None
            ran += 1
            ok = rc == want and (max_s is None or secs < max_s)
            if not ok:
                broken.append(name)
            if verbose:
                print("  %-10s exit %d (want %d) %5.1fs  %s" % (name, rc, want, secs,
                      "ok" if ok else "FAIL"))
                for line in out.strip().splitlines():
                    print("      | " + line)
        return broken if ran == len(cases) else None

    failures = 0
    print("check_production.sh against the fake server")
    broken = suite(SCRIPT, True)
    if broken is None or broken:
        failures += 1
    print("  %s\n" % ("all %d cases as expected" % len(cases) if broken == [] else
                      "BROKEN: %s" % broken))

    print("control: the old `curl -s | grep -c` on the failure cases")
    for name in ("truncated", "http500", "refused"):
        base = dict((c[0], c[1]) for c in cases)[name]
        said = old_check(base)
        reads_absent = said == "0"
        print("  %-10s old check prints %s  -> %s" % (name, said or "(nothing)",
              "reads as 'phrase absent' (the defect)" if reads_absent else "UNEXPECTED"))
        if not reads_absent:
            failures += 1
    print()

    print("live: production, %s" % APPID)
    rc, secs, out = run(SCRIPT, "https://worthit-gg.vercel.app", timeout="10")
    for line in out.strip().splitlines():
        print("      | " + line)
    print("  live exit %d %s\n" % (rc, "ok" if rc == 0 else "FAIL"))
    if rc != 0:
        failures += 1

    print("mutations: each removes one protection and must break a case")
    src = SCRIPT.read_text()
    mutants = [
        ("m1 drop -f (HTTP errors pass)", "curl -sS -f -m", "curl -sS -m"),
        ("m2 ignore curl's exit code", '  return "$rc"\n', "  return 0\n"),
        ("m3 drop -m (no timeout)", 'curl -sS -f -m "$timeout"', "curl -sS -f"),
    ]
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "evals").mkdir()
        os.symlink(REPO / "site", Path(d) / "site")
        for label, old, new in mutants:
            if src.count(old) != 1:
                print("  %-34s MUTATION DID NOT APPLY" % label)
                failures += 1
                continue
            m = Path(d) / "evals/check_production.sh"
            m.write_text(src.replace(old, new))
            broken = suite(m, False)
            if broken is None:
                failures += 1
                continue
            print("  %-34s %s" % (label, "caught: %s" % broken if broken else "NOT CAUGHT"))
            if not broken:
                failures += 1
    srv.shutdown()

    print("\n%s" % ("all checks passed" if failures == 0 else "%d FAILURES" % failures))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
