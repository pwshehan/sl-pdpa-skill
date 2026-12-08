#!/usr/bin/env python3
"""Render a PDPA audit as one self-contained HTML file (no network, standard library only).

Input is the JSON described in references/findings-schema.md (written by the auditor after
judging the scanner output). Raw scanner JSON is also accepted; its hits are shown as
"needs review" and no score is computed.

Usage: render_report.py findings.json -o PDPA-AUDIT-REPORT.html [--force]
"""
import argparse
import html
import json
import os
import sys

SEV = {"high": 0, "medium": 1, "low": 2}
STATUS_LABEL = {"fail": "Fails", "partial": "Partly meets", "pass": "Meets", "na": "Not applicable",
                "review": "Needs review"}
DISCLAIMER = ("Engineering aid, not legal advice. The score counts checks that code review could "
              "assess; it does not say the project is or is not compliant. Commencement of "
              "provisions and Authority rules must be confirmed.")


def e(x):
    return html.escape(str(x if x is not None else ""), quote=True)


def normalise(data):
    """Accept auditor JSON or raw scanner JSON; return the auditor shape."""
    if data.get("tool", "").startswith("sl-pdpa scan"):
        out = {"project": os.path.basename(data.get("target", "")) or "project",
               "summary": "Raw scanner output; no auditor judgement applied.",
               "findings": [], "positives": data.get("positive_signals", []),
               "coverage": {"files_scanned": data["summary"]["files_scanned"]}}
        for f in data["findings"]:
            out["findings"].append({
                "id": f["id"], "section": f["section"], "severity": f["severity"],
                "status": "review", "title": f["title"],
                "evidence": ["%s:%s" % (f["file"], f["line"]) if f["line"] else f["file"]],
                "why": f["evidence"], "fix": [f["advice"]], "effort": ""})
        return out
    return data


def score(findings):
    fail = sum(1 for f in findings if f.get("status") == "fail")
    part = sum(1 for f in findings if f.get("status") == "partial")
    ok = sum(1 for f in findings if f.get("status") == "pass")
    n = fail + part + ok
    if not n:
        return None, "Not scored", fail, part, ok
    pct = round(100.0 * (ok + 0.5 * part) / n)
    high_fail = any(f.get("status") == "fail" and f.get("severity") == "high" for f in findings)
    if high_fail or pct < 50:
        verdict = "Not aligned yet"
    elif pct < 85 or part or fail:
        verdict = "Partly aligned"
    else:
        verdict = "Largely aligned on what code can show"
    return pct, verdict, fail, part, ok


def list_html(items):
    items = [i for i in (items or []) if i]
    if not items:
        return ""
    return "<ul>%s</ul>" % "".join("<li>%s</li>" % e(i) for i in items)


def finding_html(f):
    st = f.get("status", "review")
    sev = f.get("severity", "")
    parts = []
    if f.get("why"):
        parts.append("<h4>What is wrong</h4><p>%s</p>" % e(f["why"]))
    if f.get("evidence"):
        parts.append("<h4>Where</h4><ul class=mono>%s</ul>" % "".join("<li>%s</li>" % e(x) for x in f["evidence"]))
    if f.get("fix"):
        parts.append("<h4>How to fix</h4>%s" % list_html(f["fix"] if isinstance(f["fix"], list) else [f["fix"]]))
    if f.get("law"):
        parts.append("<h4>What the law says</h4><p>%s</p>" % e(f["law"]))
    meta = " · ".join(x for x in (e(f.get("section")), ("effort " + e(f["effort"])) if f.get("effort") else "") if x)
    return ("<details class='row s-%s'><summary><span class='pill %s'>%s</span>"
            "<span class='sev %s'>%s</span><b>%s</b> <span class=id>%s</span></summary>"
            "<div class=body><p class=meta>%s</p>%s</div></details>") % (
        e(st), e(st), e(STATUS_LABEL.get(st, st)), e(sev), e(sev), e(f.get("title", f.get("id"))),
        e(f.get("id")), meta, "".join(parts))


def render(data):
    data = normalise(data)
    findings = sorted(data.get("findings", []),
                      key=lambda f: ({"fail": 0, "partial": 1, "review": 2, "pass": 3, "na": 4}.get(f.get("status"), 2),
                                     SEV.get(f.get("severity"), 3), f.get("id", "")))
    pct, verdict, nfail, npart, nok = score(findings)
    top = [f for f in findings if f.get("status") in ("fail", "partial")][:3]
    areas = {}
    for f in findings:
        a = f.get("area") or "General"
        areas.setdefault(a, []).append(f)

    h = ["<!doctype html><html lang=en><head><meta charset=utf-8>"
         "<meta name=viewport content='width=device-width,initial-scale=1'>"
         "<title>PDPA audit: %s</title><style>%s</style></head><body><main>" % (e(data.get("project")), CSS)]
    h.append("<header><h1>PDPA audit: %s</h1><p class=meta>Sri Lanka Personal Data Protection Act No. 9 of 2022, "
             "as amended by Act No. 22 of 2025 · %s%s</p></header>" % (
                 e(data.get("project")), e(data.get("date", "")),
                 (" · " + e(data["scope"])) if data.get("scope") else ""))
    h.append("<section class=hero><div class=score>%s</div><div><h2>%s</h2><p>%s</p>"
             "<p class=counts>%d fail · %d partly meet · %d meet</p></div></section>" % (
                 ("%d%%" % pct) if pct is not None else "–", e(verdict), e(data.get("summary", "")),
                 nfail, npart, nok))
    if top:
        h.append("<section><h2>Start here</h2><ol>%s</ol></section>" % "".join(
            "<li><b>%s</b> <span class=id>%s</span></li>" % (e(f.get("title")), e(f.get("id"))) for f in top))
    h.append("<section><h2>Findings</h2>")
    for a, fs in areas.items():
        if len(areas) > 1:
            h.append("<h3>%s</h3>" % e(a))
        h.extend(finding_html(f) for f in fs)
    h.append("</section>")
    if data.get("positives"):
        h.append("<section><h2>Controls found</h2><p class=meta>Signals only; not proof they work.</p><ul>%s</ul></section>"
                 % "".join("<li>%s <span class=id>%s</span></li>" % (e(p.get("title")), e(p.get("example", ""))) for p in data["positives"]))
    if data.get("inventory"):
        rows = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % e(r.get(k, "")) for k in
                       ("data", "where", "category", "purpose", "third_parties")) for r in data["inventory"])
        h.append("<section><h2>Personal data inventory</h2><div class=scroll><table><thead><tr><th>Data<th>Where<th>Category"
                 "<th>Purpose<th>Shared with</thead>%s</table></div></section>" % rows)
    for key, title in (("cannot_verify", "Cannot verify from code"), ("amended_notes", "Amended-law notes"),
                       ("next_steps", "Next steps")):
        if data.get(key):
            h.append("<section><h2>%s</h2>%s</section>" % (title, list_html(data[key])))
    cov = data.get("coverage") or {}
    if cov:
        h.append("<section><h2>Coverage</h2><p>%s</p></section>" % e(
            "; ".join("%s: %s" % (k.replace("_", " "), v) for k, v in cov.items())))
    h.append("<footer>%s</footer></main></body></html>" % e(DISCLAIMER))
    return "".join(h)


CSS = """
:root{color-scheme:light dark;--bg:#fff;--fg:#1c1c1e;--mut:#6b6b70;--line:#e3e3e8;--card:#f6f6f8;
--fail:#b3261e;--partial:#9a6700;--pass:#1a7f37;--rev:#3b5bdb}
@media(prefers-color-scheme:dark){:root{--bg:#18181b;--fg:#ececf1;--mut:#a0a0a8;--line:#303036;--card:#222226;
--fail:#ff8a80;--partial:#e3b341;--pass:#56d364;--rev:#8da2ff}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 -apple-system,Segoe UI,Roboto,Arial,sans-serif}
main{max-width:880px;margin:0 auto;padding:24px 16px 48px}
h1{font-size:24px;margin:0}h2{font-size:18px;margin:28px 0 8px}h3{font-size:15px;color:var(--mut);margin:18px 0 6px}
h4{margin:12px 0 4px;font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--mut)}
.meta,.counts,footer{color:var(--mut);font-size:13px}
.hero{display:flex;gap:20px;align-items:center;background:var(--card);border-radius:12px;padding:18px;margin-top:16px}
.score{font-size:44px;font-weight:700;min-width:110px;text-align:center}
.hero h2{margin:0 0 4px}.hero p{margin:4px 0}
.row{border:1px solid var(--line);border-radius:10px;margin:8px 0;background:var(--bg)}
.row summary{cursor:pointer;padding:10px 12px;list-style:none}.row summary::-webkit-details-marker{display:none}
.row .body{padding:0 14px 12px}
.pill,.sev{display:inline-block;font-size:11px;font-weight:600;border-radius:999px;padding:1px 8px;margin-right:6px}
.pill.fail{background:var(--fail);color:#fff}.pill.partial{background:var(--partial);color:#fff}
.pill.pass{background:var(--pass);color:#fff}.pill.review{background:var(--rev);color:#fff}.pill.na{background:var(--mut);color:#fff}
.sev{border:1px solid var(--line);color:var(--mut)}.sev.high{color:var(--fail)}
.id{color:var(--mut);font-size:12px;margin-left:6px}.mono{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;word-break:break-all}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
footer{margin-top:32px;border-top:1px solid var(--line);padding-top:12px}
@media print{.row{break-inside:avoid}.row .body{display:block}}
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("-o", "--output", default="PDPA-AUDIT-REPORT.html")
    ap.add_argument("--force", action="store_true", help="overwrite an existing output file")
    args = ap.parse_args(argv)
    if os.path.exists(args.output) and not args.force:
        print("refusing to overwrite %s (use --force)" % args.output, file=sys.stderr)
        return 2
    with open(args.input, encoding="utf-8") as fh:
        data = json.load(fh)
    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(render(data))
    print(args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
