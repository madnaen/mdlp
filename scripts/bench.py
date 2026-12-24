#!/usr/bin/env python3
"""Reproducible local & Peak RAM benchmark for mdlp."""
import os
import re
import shutil
import statistics
import subprocess
import tempfile
import threading
import time
from http.server import HTTPServer, SimpleHTTPRequestHandler

MDLP = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "mdlp"))
PORT = 18940


def bench(cmd, runs=15, warmup=3, rm=None):
    for _ in range(warmup):
        if rm and os.path.exists(rm):
            os.remove(rm)
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ts = []
    for _ in range(runs):
        if rm and os.path.exists(rm):
            os.remove(rm)
        t0 = time.perf_counter()
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ts.append((time.perf_counter() - t0) * 1000.0)
    return statistics.median(ts), min(ts)


def peak_ram_mb(cmd, rm=None):
    if rm and os.path.exists(rm):
        os.remove(rm)
    if os.path.exists("/usr/bin/time"):
        r = subprocess.run(["/usr/bin/time", "-l"] + cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        m = re.search(r"(\d+)\s+maximum resident set size", r.stderr)
        if m:
            return int(m.group(1)) / (1024 * 1024)
    return None


def main():
    root = tempfile.mkdtemp(prefix="mdlp_bench_")
    www = os.path.join(root, "www")
    os.makedirs(www)
    with open(os.path.join(www, "big.mp4"), "wb") as f:
        f.write(b"MDLP_BENCH_DATA_" * (10 * 1024 * 1024 // 16))
    with open(os.path.join(www, "page.html"), "w") as f:
        f.write(f'<html><head><meta property="og:title" content="Bench" /><meta property="og:video" content="http://127.0.0.1:{PORT}/big.mp4" /></head></html>')

    class Quiet(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=www, **kw)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", PORT), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    out_f = os.path.join(root, "out.mp4")
    sz_kb = os.path.getsize(MDLP) / 1024.0
    print(f"mdlp binary size: {sz_kb:.1f} KB\n")
    print(f"{'Benchmark':<28s} {'Median':>10s} {'Min':>10s}")
    print("-" * 50)
    for label, cmd, runs, rm in [
        ("Cold startup (--version)", [MDLP, "--version"], 15, None),
        ("Help output (--help)", [MDLP, "--help"], 15, None),
        ("Local HTML extract + -F", [MDLP, f"http://127.0.0.1:{PORT}/page.html", "-F"], 15, None),
        ("Local HTML extract + -j", [MDLP, f"http://127.0.0.1:{PORT}/page.html", "-j"], 15, None),
        ("10MB HTTP download", [MDLP, f"http://127.0.0.1:{PORT}/big.mp4", "-o", out_f], 10, out_f),
    ]:
        med, mn = bench(cmd, runs=runs, rm=rm)
        print(f"{label:<28s} {med:>8.2f}ms {mn:>8.2f}ms")

    ram = peak_ram_mb([MDLP, f"http://127.0.0.1:{PORT}/big.mp4", "-o", out_f], rm=out_f)
    if ram is not None:
        print(f"\nPeak RAM (10MB download): {ram:.2f} MB")

    srv.shutdown()
    shutil.rmtree(root)


if __name__ == "__main__":
    main()
