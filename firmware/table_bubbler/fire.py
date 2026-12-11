#!/usr/bin/env python3
"""Fire the table bubbler over WiFi. Stand-in for the photo-booth Pi.

    fire.py            fire for 3 s
    fire.py 1.5        fire for 1.5 s (capped at 10 s by the firmware)
    fire.py --status   battery, firing, signal
    fire.py --stop     blower off now
    --host H           default bubbler.local; use 192.168.4.1 on its own network

Standard library only, so the same file runs on the Pi unchanged.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request


def call(host: str, path: str, timeout: float = 3.0) -> dict:
    url = f"http://{host}{path}"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:   # 409 cutoff, 400 bad ms
        return json.loads(e.read())


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("seconds", nargs="?", type=float, default=3.0)
    p.add_argument("--host", default="bubbler.local")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--status", action="store_true")
    g.add_argument("--stop", action="store_true")
    a = p.parse_args()

    if a.status:
        path = "/status"
    elif a.stop:
        path = "/stop"
    else:
        path = f"/fire?ms={max(1, round(a.seconds * 1000))}"

    try:
        reply = call(a.host, path)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        print(f"can't reach {a.host}: {e}", file=sys.stderr)
        return 2

    print(json.dumps(reply, indent=2))
    return 0 if reply.get("ok", True) else 1


if __name__ == "__main__":
    sys.exit(main())
