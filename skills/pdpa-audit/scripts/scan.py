#!/usr/bin/env python3
"""Static scanner for Sri Lanka PDPA (Act No. 9 of 2022, as amended by Act No. 22 of 2025).

Dependency-free (Python 3.8+). Finds code-level signals; it cannot prove compliance.
Findings are tagged "likely" (probable problem) or "review" (needs a human or Claude to judge).

Usage:
  scan.py PATH [--format json|md] [--exclude GLOB ...] [--fail-on high|medium|none] [--output FILE]
"""
import argparse
import fnmatch
import json
import os
import re
import stat
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "env", "dist", "build", "__pycache__",
             "vendor", "target", ".next", ".nuxt", "coverage", ".idea", ".gradle", "Pods",
             ".terraform", "site-packages", ".tox", ".claude", ".cursor", ".vscode"}
TEXT_EXT = {".py", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".java", ".kt", ".kts", ".go",
            ".rb", ".php", ".cs", ".swift", ".m", ".dart", ".rs", ".scala", ".sql", ".prisma",
            ".graphql", ".yml", ".yaml", ".json", ".toml", ".ini", ".cfg", ".conf", ".env",
            ".html", ".htm", ".vue", ".svelte", ".tf", ".xml", ".gradle", ".properties", ".sh",
            ".md", ".txt", ".rst", ".erb", ".twig", ".blade", ".cshtml", ".razor"}
DOC_EXT = {".md", ".txt", ".rst"}
SKIP_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Pipfile.lock",
              "composer.lock", "Gemfile.lock", "Cargo.lock", "go.sum", "rules.json"}
OWN_OUTPUT = ("PDPA-AUDIT-REPORT", "PDPA-FIX-PLAN")  # never audit our own reports
MAX_BYTES = 1_000_000
SEV_ORDER = {"high": 0, "medium": 1, "low": 2}
MAX_PER_RULE_TOTAL = 40


def load_rules(path=None):
    with open(path or os.path.join(HERE, "rules.json"), encoding="utf-8") as fh:
        return json.load(fh)


def load_ignore(root):
    patterns = []
    p = os.path.join(root, ".pdpaignore")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#"):
                    patterns.append(line)
    return patterns


def ignored(rel, patterns):
    rel = rel.replace(os.sep, "/")
    return any(fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(os.path.basename(rel), pat)
               or rel.startswith(pat.rstrip("/") + "/") for pat in patterns)


GOV_NAME_RX = re.compile(r"(privacy|terms|dpia|ropa|breach|incident|gdpr|pdpa|data[-_ ]?(protection|subject)|retention|dsr|subject[-_ ]?request|erasure)", re.I)


def iter_files(root, patterns, gov=None):
    if os.path.isfile(root):
        yield root, os.path.basename(root)
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root)
            if name in SKIP_FILES or name.startswith(OWN_OUTPUT) or ignored(rel, patterns):
                continue
            ext = os.path.splitext(name)[1].lower()
            if gov is not None and GOV_NAME_RX.search(name) and ext in (TEXT_EXT | {".pdf", ".docx", ".doc", ".odt", ".rtf"}):
                gov.append(rel.replace(os.sep, "/"))
            if ext not in TEXT_EXT and not name.startswith(".env"):
                continue
            try:
                st = os.lstat(full)  # lstat: never follow symlinks out of the project
            except OSError:
                continue
            if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_BYTES:
                continue
            yield full, rel


def read_text(path):
    try:
        with open(path, encoding="utf-8", errors="strict") as fh:
            return fh.read()
    except (UnicodeDecodeError, OSError):
        return None


EMAIL_RX = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
LONG_TOKEN_RX = re.compile(r"(?=[A-Za-z0-9_\-+/]*\d)(?=[A-Za-z0-9_\-+/]*[A-Za-z])[A-Za-z0-9_\-+/]{32,}=*")
URL_CREDS_RX = re.compile(r"(://)[^/\s:@]+:[^/\s@]+@")


def sanitize(line, env_file=False):
    """Evidence is never allowed to carry personal data or secrets into a report."""
    line = line.strip()
    if env_file and "=" in line and not line.startswith("#"):
        return line.split("=", 1)[0] + "=<redacted>"  # .env files: key names only
    line = URL_CREDS_RX.sub(r"\1<redacted>@", line)
    line = EMAIL_RX.sub("<email>", line)
    return LONG_TOKEN_RX.sub("<redacted>", line)


def redact(line, rule_pattern):
    line = re.sub(r"(['\"])[^'\"]{4,}(['\"])", r"\1****\2", line)
    return re.sub(r"AKIA[0-9A-Z]{16}", "AKIA****", line)


def scan(root, rules, extra_excludes=()):
    patterns = load_ignore(root if os.path.isdir(root) else os.path.dirname(root)) + list(extra_excludes)
    compiled = []
    for r in rules["line_rules"]:
        compiled.append((r, re.compile(r["pattern"], re.I),
                         re.compile(r["ignore_if"], re.I) if r.get("ignore_if") else None,
                         re.compile(r["skip_path"], re.I) if r.get("skip_path") else None))

    findings, groups_seen, files_scanned = [], set(), 0
    per_rule_total, truncated = {}, {}
    corpus = []  # (rel, text) for absence checks

    gov_files = []
    for full, rel in iter_files(root, patterns, gov_files):
        text = read_text(full)
        if text is None:
            continue
        files_scanned += 1
        corpus.append((rel, text))
        ext = os.path.splitext(full)[1].lower()
        is_doc = ext in DOC_EXT
        per_file = {}
        for lineno, line in enumerate(text.splitlines(), 1):
            if len(line) > 600:
                continue
            stripped = line.lstrip()
            is_comment = stripped.startswith(("//", "#", "*", "/*", "<!--"))
            blanked = None
            for rule, rx, ign, skp in compiled:
                if is_doc and not rule.get("include_docs"):
                    continue
                if skp and skp.search(rel.replace(os.sep, "/")):
                    continue
                if rule.get("skip_comments") and is_comment:
                    continue
                subject = line
                if rule.get("strip_strings"):
                    if blanked is None:
                        blanked = re.sub(r"(['\"`])(?:\\.|(?!\1).)*\1", '""', line)
                    subject = blanked
                if not rx.search(subject):
                    continue
                if ign and ign.search(line):
                    continue
                rid = rule["id"]
                if rule.get("group"):
                    groups_seen.add(rule["group"])
                if per_file.get(rid, 0) >= rule.get("max_per_file", 5):
                    truncated[rid] = truncated.get(rid, 0) + 1
                    continue
                if per_rule_total.get(rid, 0) >= MAX_PER_RULE_TOTAL:
                    truncated[rid] = truncated.get(rid, 0) + 1
                    continue
                per_file[rid] = per_file.get(rid, 0) + 1
                per_rule_total[rid] = per_rule_total.get(rid, 0) + 1
                ev = sanitize(line, os.path.basename(full).startswith(".env"))
                if rule.get("redact"):
                    ev = redact(ev, rule["pattern"])
                findings.append({
                    "id": rid, "checklist": rule["checklist"], "section": rule["section"],
                    "severity": rule["severity"], "confidence": rule["confidence"],
                    "title": rule["title"], "file": rel.replace(os.sep, "/"), "line": lineno,
                    "evidence": ev[:180], "advice": rule["advice"]})

    # Absence rules: only meaningful when personal data (or the named signal) is present.
    for rule in rules["absence_rules"]:
        req = rule.get("requires")
        if req and req not in groups_seen:
            continue
        sig = rule.get("requires_signal")
        if sig:
            srx = re.compile(sig, re.I)
            if not any(srx.search(t) for _, t in corpus):
                continue
        prx = re.compile(rule["present"], re.I)
        if any(prx.search(t) for _, t in corpus):
            continue
        sev, title = rule["severity"], rule["title"]
        ev = "Searched %d files; no matching signal found." % files_scanned
        if rule.get("gov_files"):
            grx = re.compile(rule["gov_files"], re.I)
            hit = [g for g in gov_files if grx.search(os.path.basename(g))]
            if hit:
                sev = "low"
                title += " (in code); a policy document exists"
                ev = "No code signal, but found: %s. Confirm it is current and reachable." % ", ".join(hit[:3])
        findings.append({
            "id": rule["id"], "checklist": rule["checklist"], "section": rule["section"],
            "severity": sev, "confidence": rule["confidence"],
            "title": title, "file": "(project-wide)", "line": 0,
            "evidence": ev, "advice": rule["advice"]})

    # Presence rules: credit controls that are in place (not proof they are effective).
    positives = []
    for rule in rules.get("presence_rules", []):
        prx = re.compile(rule["pattern"], re.I)
        nfiles, first = 0, None
        for rel, text in corpus:
            if os.path.splitext(rel)[1].lower() in DOC_EXT:
                continue  # documentation is not evidence of a control
            m = prx.search(text)
            if m:
                nfiles += 1
                if first is None:
                    first = "%s:%d" % (rel.replace(os.sep, "/"), text.count("\n", 0, m.start()) + 1)
        if nfiles:
            positives.append({"id": rule["id"], "area": rule["area"], "title": rule["title"],
                              "files": nfiles, "example": first})

    findings.sort(key=lambda f: (SEV_ORDER[f["severity"]], f["confidence"] != "likely", f["id"], f["file"], f["line"]))
    summary = {"files_scanned": files_scanned, "signals": sorted(groups_seen),
               "total": len(findings), "truncated": truncated,
               "governance_files": gov_files[:30]}
    for sev in SEV_ORDER:
        for conf in ("likely", "review"):
            summary["%s_%s" % (sev, conf)] = sum(1 for f in findings if f["severity"] == sev and f["confidence"] == conf)
    return {"tool": "sl-pdpa scan", "rules_version": rules.get("version"),
            "target": os.path.abspath(root), "summary": summary, "findings": findings,
            "positive_signals": positives}


def to_markdown(result):
    s = result["summary"]
    out = ["# PDPA scan results", "",
           "Target: `%s`  " % result["target"],
           "Files scanned: %d. Personal-data signals: %s." % (
               s["files_scanned"], ", ".join(s["signals"]) or "none detected (verify manually)"), "",
           "> Static signals only. 'likely' = probable problem; 'review' = needs judgement. "
           "Not legal advice; see references/sources.md.", "",
           "| Severity | Likely | Review |", "|---|---|---|"]
    for sev in SEV_ORDER:
        out.append("| %s | %d | %d |" % (sev, s[sev + "_likely"], s[sev + "_review"]))
    out += ["", "## Findings", "",
            "| ID | Section | Sev | Conf | Location | Evidence |", "|---|---|---|---|---|---|"]
    for f in result["findings"]:
        loc = f["file"] if f["line"] == 0 else "%s:%d" % (f["file"], f["line"])
        ev = f["evidence"].replace("|", "\\|").replace("`", "'")
        out.append("| %s | %s | %s | %s | `%s` | %s |" % (f["id"], f["section"], f["severity"], f["confidence"], loc, ev))
    if result.get("positive_signals"):
        out += ["", "## Controls found (signals, not proof they work)", "",
                "| Area | Signal | Files | Example |", "|---|---|---|---|"]
        for p in result["positive_signals"]:
            out.append("| %s | %s | %d | `%s` |" % (p["area"], p["title"], p["files"], p["example"]))
    if s.get("governance_files"):
        out += ["", "Governance documents by filename: " + ", ".join("`%s`" % g for g in s["governance_files"])]
    seen, adv = set(), []
    for f in result["findings"]:
        if f["id"] not in seen:
            seen.add(f["id"])
            adv.append("- **%s** (%s, %s): %s" % (f["id"], f["checklist"], f["title"], f["advice"]))
    out += ["", "## Advice by rule", ""] + adv
    if s["truncated"]:
        out += ["", "Truncated extra hits: " + ", ".join("%s +%d" % kv for kv in sorted(s["truncated"].items()))]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--format", choices=["json", "md"], default="json")
    ap.add_argument("--exclude", action="append", default=[], help="glob to skip (repeatable)")
    ap.add_argument("--rules", help="alternate rules.json")
    ap.add_argument("--fail-on", choices=["high", "medium", "none"], default="none",
                    help="exit 1 if a 'likely' finding of at least this severity exists")
    ap.add_argument("--output", help="write to file instead of stdout")
    args = ap.parse_args(argv)
    if not os.path.exists(args.path):
        print("path not found: %s" % args.path, file=sys.stderr)
        return 2
    result = scan(args.path, load_rules(args.rules), args.exclude)
    text = json.dumps(result, indent=2) if args.format == "json" else to_markdown(result)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    if args.fail_on != "none":
        limit = SEV_ORDER[args.fail_on]
        if any(f["confidence"] == "likely" and SEV_ORDER[f["severity"]] <= limit for f in result["findings"]):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
