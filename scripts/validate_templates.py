#!/usr/bin/env python3
"""Static checks for the Zabbix templates in templates/<category>/<name>/.

Usage: validate_templates.py [repo_root]    (exit 1 when any check fails)
"""
import re
import sys
from pathlib import Path

import yaml

UUID_RE = re.compile(r"^[0-9a-f]{32}$")
UUID4_RE = re.compile(r"^[0-9a-f]{12}4[0-9a-f]{3}[89ab][0-9a-f]{15}$")  # Zabbix import requires UUIDv4
MACRO_RE = re.compile(r"\{\$([A-Z0-9_.]+)(?::[^}]*)?\}")

# Private data patterns, checked on every template and README file.
PRIVATE_PATTERNS = {
    "RFC1918/link-local IP": re.compile(
        r"(?<![\d.])(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])|169\.254)\.\d{1,3}\.\d{1,3}(?![\d])"
    ),
    "email address": re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    "homelab hostname": re.compile(
        r"\b(?:pdu|ups|zabbix|pve|pvehost|obs|devbox|ts-dev|udm|nas|switch|sw|ap)\d{2,}\b", re.I
    ),
    "public IPv4": re.compile(
        r"(?<![\d.])(?!(?:0|10|127|169|172|192|2[2-5]\d)\.)\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(?![\d.])"
    ),
}
# OIDs (1.3.6.1.4.1...) look like IPs; they are removed before the IP checks.
OID_RE = re.compile(r"\b\d+(?:\.\d+){5,}\b")

SECRET_MACRO_RE = re.compile(r"COMMUNITY|PASSWORD|PASSPHRASE|SECRET|TOKEN|API[_.]?KEY|PRIV|AUTH", re.I)
PLACEHOLDER_VALUES = {"", "public", "changeme", "change-me", "secret", "<community>", "<password>", "<secret>", "<token>"}
# Values of secret-looking macros that are numbers/keywords, not secrets (e.g. threshold macros).
BENIGN_SECRET_SUFFIX = re.compile(r"(PROTOCOL|PROTO|TYPE|LEVEL|ENABLED|MODE)$", re.I)


def walk(node, path=""):
    """Yield (path, key, value) for every mapping entry, recursively."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield path, k, v
            yield from walk(v, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{path}[{i}]")


def walk_strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from walk_strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk_strings(v)


def check_template_dir(d: Path, errors: list):
    readme = d / "README.md"
    if not readme.is_file():
        errors.append(f"{d}: README.md missing")
    files = sorted(d.glob("template_*.yaml"))
    if len(files) != 1:
        errors.append(f"{d}: expected exactly one template_*.yaml, found {len(files)}")
    others = [p.name for p in d.glob("*.y*ml") if p not in files]
    if others:
        errors.append(f"{d}: unexpected YAML files {others} (name must be template_*.yaml)")
    return files


def check_private(path: Path, errors: list):
    text = OID_RE.sub("OID", path.read_text(encoding="utf-8"))
    for label, rx in PRIVATE_PATTERNS.items():
        if label == "public IPv4" and path.suffix == ".md":
            continue  # READMEs carry firmware versions such as 4.3.13.5
        for m in rx.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            errors.append(f"{path}:{line}: {label} found: {m.group(0)!r}")


def check_template_file(path: Path, uuids: dict, names: dict, errors: list):
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        errors.append(f"{path}: invalid YAML: {e}")
        return
    ze = (doc or {}).get("zabbix_export") if isinstance(doc, dict) else None
    if not isinstance(ze, dict):
        errors.append(f"{path}: top-level zabbix_export missing")
        return
    if str(ze.get("version")) != "8.0":
        errors.append(f"{path}: zabbix_export.version is {ze.get('version')!r}, expected '8.0'")

    for p, k, v in walk(ze):
        if k == "uuid":
            if not isinstance(v, str) or not UUID_RE.match(v):
                errors.append(f"{path}: {p}: uuid {v!r} is not 32 lowercase hex")
                continue
            if not UUID4_RE.match(v):
                errors.append(f"{path}: {p}: uuid {v} is not a UUIDv4 (Zabbix rejects it on import)")
            if p.startswith("/template_groups"):
                # the same group (same name) may be declared by several templates
                gname = ze["template_groups"][int(re.search(r"\[(\d+)\]", p).group(1))].get("name")
                if uuids.setdefault(v, gname) != gname:
                    errors.append(f"{path}: {p}: group uuid {v} used for different groups")
                continue
            if v in uuids:
                errors.append(f"{path}: {p}: uuid {v} duplicates {uuids[v]}")
            else:
                uuids[v] = f"{path}:{p}"

    templates = ze.get("templates") or []
    if not templates:
        errors.append(f"{path}: no templates defined")
    for t in templates:
        tname = t.get("template")
        if tname in names:
            errors.append(f"{path}: template name {tname!r} duplicates {names[tname]}")
        names[tname] = str(path)
        if t.get("name") and t["name"] != tname and t["name"] in names:
            errors.append(f"{path}: visible name {t['name']!r} duplicates {names[t['name']]}")
        if t.get("name"):
            names.setdefault(t["name"], str(path))

        if not t.get("dashboards"):
            errors.append(f"{path}: template {tname!r} has no dashboard (every template must include one)")

        defined = {m["macro"] for m in t.get("macros") or []}
        defined_names = {MACRO_RE.fullmatch(m).group(1) for m in defined if MACRO_RE.fullmatch(m)}
        body = {k: v for k, v in t.items() if k != "macros"}
        used = set()
        for s in walk_strings(body):
            used.update(MACRO_RE.findall(s))
        for name in sorted(used - defined_names):
            errors.append(f"{path}: template {tname!r} uses macro {{${name}}} that it does not define")

        for m in t.get("macros") or []:
            mname, val = m["macro"], str(m.get("value", ""))
            if m.get("type") in ("SECRET_TEXT", "VAULT"):
                if val:
                    errors.append(f"{path}: secret macro {mname} must not carry a value")
                continue
            base = mname.strip("{}$").split(":")[0]
            if SECRET_MACRO_RE.search(base) and not BENIGN_SECRET_SUFFIX.search(base):
                if val.strip().lower() not in PLACEHOLDER_VALUES:
                    errors.append(f"{path}: macro {mname} looks like a credential, value must be a placeholder or 'public'")


def main(argv):
    root = Path(argv[1] if len(argv) > 1 else ".").resolve()
    tdir = root / "templates"
    errors, uuids, names = [], {}, {}
    dirs = sorted({p.parent for p in tdir.rglob("*.y*ml")} | {p.parent for p in tdir.rglob("README.md")})
    if not dirs:
        errors.append(f"{tdir}: no templates found")
    for d in dirs:
        if d.parent == tdir:
            errors.append(f"{d}: templates must live in templates/<category>/<name>/")
            continue
        for f in check_template_dir(d, errors):
            check_template_file(f, uuids, names, errors)
        for f in list(d.glob("*.y*ml")) + list(d.glob("*.md")):
            check_private(f, errors)
    for e in errors:
        print(f"ERROR {e}")
    print(f"{len(dirs)} template dir(s), {len(uuids)} uuid(s), {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
