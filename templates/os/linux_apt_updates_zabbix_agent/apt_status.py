#!/usr/bin/env python3
"""Write the APT update state of this host to /var/lib/apt-status/status.json for Zabbix (template "Linux APT updates").

Read only towards apt: `apt-get -s dist-upgrade` (simulation) and `apt-mark showhold`. It never runs apt update, install or upgrade.
Counted: upgrades apt would do now (held and phased updates are not in the simulation). Run as root by apt-status.timer.
reboot_required: /var/run/reboot-required exists, or /boot holds a newer kernel of the running flavour (Proxmox VE writes no flag file).
*_since: when the condition was first seen (kept between runs, 0 when it does not apply).
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import time

INST = re.compile(r"^Inst (\S+) \[[^\]]*\] \((.*)\)")


def run(*argv):
    return subprocess.run(argv, check=True, capture_output=True, text=True, env=dict(os.environ, LC_ALL="C")).stdout


def mtime(path):
    try:
        return int(path.stat().st_mtime)
    except OSError:
        return 0


def newer_kernel(root):
    running = run("uname", "-r").strip()
    flavour = lambda v: re.sub(r"^\d+(\.\d+)*(-\d+)?", "", v)
    for image in (root / "boot").glob("vmlinuz-*"):  # none in a container
        version = image.name[len("vmlinuz-"):]
        if flavour(version) == flavour(running) and version != running and subprocess.run(
                ["dpkg", "--compare-versions", version, "gt", running]).returncode == 0:
            return True
    return False


def collect(root, previous, now):
    packages, security = [], []
    for line in run("apt-get", "-s", "-o", "Debug::NoLocking=true", "dist-upgrade").splitlines():
        m = INST.match(line)
        if m:
            packages.append(m[1])
            if re.search(r"-security\b|Debian-Security", m[2]):
                security.append(m[1])
    held = len(run("apt-mark", "showhold").split())
    reboot = int((root / "var/run/reboot-required").exists() or newer_kernel(root))
    lists = max(mtime(root / "var/lib/apt-status/update-success"), mtime(root / "var/lib/apt/periodic/update-success-stamp"))
    since = lambda key, on: (previous.get(key) or now) if on else 0
    return {"collected": now, "pending": len(packages), "security": len(security), "held": held,
            "reboot_required": reboot, "reboot_since": since("reboot_since", reboot),
            "security_since": since("security_since", security),
            "lists_updated": lists or mtime(root / "var/lib/apt/lists/partial"),
            # sort key of the overview: security updates first, then a pending reboot, then the number of updates
            "urgency": len(security) * 10000 + reboot * 1000 + min(len(packages), 999),
            "packages": "\n".join(sorted(packages)), "security_packages": "\n".join(sorted(security))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/", help="for the tests")
    ap.add_argument("--now", type=int, default=None, help="for the tests")
    args = ap.parse_args()
    root = pathlib.Path(args.root)
    out = root / "var/lib/apt-status/status.json"
    try:
        previous = json.loads(out.read_text())
    except (OSError, ValueError):
        previous = {}
    state = collect(root, previous, args.now or int(time.time()))  # an apt error ends here: the old file stays and goes stale
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(state) + "\n")
    tmp.chmod(0o644)
    tmp.replace(out)


if __name__ == "__main__":
    main()
