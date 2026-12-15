#!/usr/bin/env python3
"""Import every template into a running Zabbix (default Admin account of a throwaway container).

Usage: import_templates.py <api_url> <repo_root> [--wait SECONDS]
Fails (exit 1) on the first API error and when an imported template cannot be read back.
"""
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import yaml

RULES = {
    "template_groups": {"createMissing": True, "updateExisting": True},
    "host_groups": {"createMissing": True, "updateExisting": True},
    "templates": {"createMissing": True, "updateExisting": True},
    "valueMaps": {"createMissing": True, "updateExisting": True, "deleteMissing": False},
    "templateDashboards": {"createMissing": True, "updateExisting": True, "deleteMissing": False},
    "templateLinkage": {"createMissing": True, "deleteMissing": False},
    "items": {"createMissing": True, "updateExisting": True, "deleteMissing": False},
    "discoveryRules": {"createMissing": True, "updateExisting": True, "deleteMissing": False},
    "triggers": {"createMissing": True, "updateExisting": True, "deleteMissing": False},
    "graphs": {"createMissing": True, "updateExisting": True, "deleteMissing": False},
    "httptests": {"createMissing": True, "updateExisting": True, "deleteMissing": False},
}


class Api:
    def __init__(self, url):
        self.url, self.token, self.n = url, None, 0

    def call(self, method, params):
        self.n += 1
        body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": self.n}).encode()
        headers = {"Content-Type": "application/json-rpc"}
        if self.token and method not in ("apiinfo.version", "user.login"):
            headers["Authorization"] = f"Bearer {self.token}"
        req = urllib.request.Request(self.url, body, headers)
        with urllib.request.urlopen(req, timeout=30) as r:
            resp = json.load(r)
        if "error" in resp:
            e = resp["error"]
            raise RuntimeError(f"{method}: {e.get('message')} {e.get('data')}")
        return resp["result"]


def wait_for_api(api, seconds):
    deadline, last = time.time() + seconds, None
    while time.time() < deadline:
        try:
            return api.call("apiinfo.version", {})
        except (urllib.error.URLError, OSError, RuntimeError, ValueError) as e:
            last = e
            time.sleep(5)
    raise SystemExit(f"Zabbix API not ready after {seconds}s: {last}")


def main(argv):
    url, root = argv[1], Path(argv[2])
    wait = int(argv[4]) if len(argv) > 4 and argv[3] == "--wait" else 300
    api = Api(url)
    print("Zabbix version:", wait_for_api(api, wait))
    # The frontend answers before the schema import has finished: retry the login too.
    deadline = time.time() + wait
    while True:
        try:
            api.token = api.call("user.login", {"username": "Admin", "password": "zabbix"})
            break
        except (RuntimeError, urllib.error.URLError, OSError) as e:
            if time.time() > deadline:
                raise SystemExit(f"login failed: {e}")
            time.sleep(5)

    failed, expected = 0, []
    for f in sorted(root.glob("templates/*/*/template_*.yaml")):
        source = f.read_text(encoding="utf-8")
        expected += [t["template"] for t in yaml.safe_load(source)["zabbix_export"]["templates"]]
        try:
            api.call("configuration.import", {"format": "yaml", "rules": RULES, "source": source})
            print(f"OK    {f}")
        except RuntimeError as e:
            failed += 1
            print(f"FAIL  {f}: {e}")
    if not failed:
        found = {t["host"] for t in api.call("template.get", {"output": ["host"], "filter": {"host": expected}})}
        for name in expected:
            if name not in found:
                failed += 1
                print(f"FAIL  template {name!r} not present after import")
        for t in api.call("template.get", {"output": ["host"], "filter": {"host": expected}, "selectDashboards": ["name"]}):
            if not t["dashboards"]:
                failed += 1
                print(f"FAIL  template {t['host']!r} imported without a dashboard")
    print(f"{len(expected)} template(s), {failed} failure(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
