"""CLI for ladybird-compat-dashboard."""
import argparse
import json
import os
import sys
import time

try:
    from ladybird_wd.client import LadybirdWebDriver
except ImportError:
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "client", os.path.join(os.path.dirname(__file__), "..", "..", "57-ladybird-webdriver-tools", "ladybird_wd", "client.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    LadybirdWebDriver = m.LadybirdWebDriver

DEFAULT_DRIVER = "/Applications/Ladybird.app/Contents/MacOS/ladybird-driver"


def _driver():
    env = os.environ.get("LADYBIRD_DRIVER")
    if env and os.path.exists(env):
        return env
    if os.path.exists(DEFAULT_DRIVER):
        return DEFAULT_DRIVER
    return "ladybird-driver"


def cmd_run(args):
    urls = []
    with open(args.file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                urls.append(line)
    d = LadybirdWebDriver(binary=_driver())
    d.start()
    results = []
    try:
        for url in urls:
            r = {"url": url, "ok": False, "title": "", "error": "", "elapsed": 0}
            try:
                d.new_session()
                t0 = time.time()
                d.navigate(url)
                time.sleep(args.wait)
                r["title"] = d.title()
                r["elapsed"] = round(time.time() - t0, 2)
                r["ok"] = True
            except Exception as e:
                r["error"] = str(e)
            finally:
                if d.session_id:
                    try:
                        d._request("DELETE", f"/session/{d.session_id}")
                    except Exception:
                        pass
                    d.session_id = None
            results.append(r)
            print(f"{'OK ' if r['ok'] else 'ERR'} {url}")
    finally:
        d.stop()

    # write JSON
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    # write markdown dashboard
    ok = sum(1 for r in results if r["ok"])
    md = ["# Ladybird Compatibility Dashboard", "", f"Generated: {time.strftime('%Y-%m-%d %H:%M')}", "",
          f"**{ok}/{len(results)}** sites loaded successfully.", "", "| URL | Status | Title | Elapsed |", "|---|---|---|---|"]
    for r in results:
        status = "✅" if r["ok"] else "❌"
        md.append(f"| {r['url']} | {status} | {r['title'] or r['error']} | {r['elapsed']}s |")
    with open(args.md, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(f"\nWrote {args.json} and {args.md}")
    print(f"{ok}/{len(results)} succeeded")
    sys.exit(0 if ok == len(results) else 1)


def main():
    p = argparse.ArgumentParser(prog="ladybird-compat", description="Ladybird site compatibility dashboard")
    sub = p.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("run", help="Run compatibility checks")
    pr.add_argument("file", help="File with one URL per line")
    pr.add_argument("--wait", type=float, default=3.0)
    pr.add_argument("--json", default="compat.json")
    pr.add_argument("--md", default="compat.md")
    pr.set_defaults(func=cmd_run)
    args = p.parse_args()
    try:
        args.func(args)
    except Exception as e:
        print(f"error: {e}", file=sys.stderr); sys.exit(1)


if __name__ == "__main__":
    main()
