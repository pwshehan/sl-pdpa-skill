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


def fid(f):
    return "f-" + "".join(c if c.isalnum() else "-" for c in str(f.get("id", "")))


def finding_html(f):
    st = f.get("status", "review")
    sev = f.get("severity", "")
    left, right = [], []
    if f.get("why"):
        left.append("<h4>What is wrong</h4><p>%s</p>" % e(f["why"]))
    if f.get("evidence"):
        left.append("<h4>Where</h4><ul class=paths>%s</ul>" % "".join("<li>%s</li>" % e(x) for x in f["evidence"]))
    fix = f.get("fix")
    if fix:
        right.append("<h4>How to fix</h4>%s" % list_html(fix if isinstance(fix, list) else [fix]))
    if f.get("law"):
        right.append("<h4>What the law says</h4><p>%s</p>" % e(f["law"]))
    effort = ("%s effort" % e(f["effort"])) if f.get("effort") else ""
    side = "".join("<span>%s</span>" % x for x in (("%s severity" % e(sev)) if sev else "", e(f.get("section")), effort) if x)
    return ("<details class='item %s' id='%s' data-status='%s'><summary>"
            "<span class=st>%s</span><span class=ttl>%s</span>"
            "<span class=side>%s<span class=fid>%s</span></span></summary>"
            "<div class=detail><div>%s</div><div>%s</div></div></details>") % (
        e(st), e(fid(f)), e(st), e(STATUS_LABEL.get(st, st)), e(f.get("title", f.get("id"))),
        side, e(f.get("id")), "".join(left), "".join(right))


def strip_html(nfail, npart, nok, nrev):
    segs = [("fail", nfail, "fail"), ("partial", npart, "partly meet"), ("pass", nok, "meet"), ("review", nrev, "need review")]
    segs = [x for x in segs if x[1]]
    if not segs:
        return ""
    bar = "".join("<i class=%s style='flex:%d'></i>" % (c, n) for c, n, _ in segs)
    label = ", ".join("%d %s" % (n, t) for _, n, t in segs)
    legend = "".join("<li class=%s>%d %s</li>" % (c, n, t) for c, n, t in segs)
    return "<div class=strip role=img aria-label='%s'>%s</div><ul class=legend>%s</ul>" % (e(label), bar, legend)


def render(data):
    data = normalise(data)
    findings = sorted(data.get("findings", []),
                      key=lambda f: ({"fail": 0, "partial": 1, "review": 2, "pass": 3, "na": 4}.get(f.get("status"), 2),
                                     SEV.get(f.get("severity"), 3), f.get("id", "")))
    pct, verdict, nfail, npart, nok = score(findings)
    nrev = sum(1 for f in findings if f.get("status") == "review")
    if pct is None and nrev:
        verdict = "%d items to review" % nrev
    top = [f for f in findings if f.get("status") in ("fail", "partial")][:3]
    areas = {}
    for f in findings:
        areas.setdefault(f.get("area") or "General", []).append(f)

    facts = [("Date", data.get("date")), ("Scope", data.get("scope")), ("Role", data.get("role")),
             ("Law", "Personal Data Protection Act No. 9 of 2022, as amended by Act No. 22 of 2025")]
    dl = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (e(k), e(v)) for k, v in facts if v)

    h = ["<!doctype html><html lang=en><head><meta charset=utf-8>"
         "<meta name=viewport content='width=device-width,initial-scale=1'>"
         "<title>PDPA audit: %s</title><style>%s</style></head><body><main>" % (e(data.get("project")), CSS)]
    h.append("<header><h1>PDPA audit</h1><p class=project>%s</p><dl class=facts>%s</dl></header>" % (
        e(data.get("project")), dl))
    h.append("<section class=verdict aria-labelledby=v><h2 id=v>%s</h2><p class=lede>%s</p>%s%s</section>" % (
        e(verdict), e(data.get("summary", "")), strip_html(nfail, npart, nok, nrev),
        ("<p class=score>Score %d%%. Items that meet count in full, items that partly meet count half.</p>" % pct)
        if pct is not None else ""))
    if top:
        h.append("<section><h2>Fix these first</h2><ol class=first>%s</ol></section>" % "".join(
            "<li><a href='#%s'>%s</a></li>" % (e(fid(f)), e(f.get("title"))) for f in top))
    h.append("<section id=findings><h2>Findings</h2><div class=filters id=filters></div>")
    for a, fs in areas.items():
        if len(areas) > 1:
            h.append("<h3>%s <span class=n>%d</span></h3>" % (e(a), len(fs)))
        h.append("<div class=ledger>%s</div>" % "".join(finding_html(f) for f in fs))
    h.append("</section>")
    if data.get("positives"):
        h.append("<section><h2>Controls found</h2><p class=note>Signals in the code. They show a control exists, not that it is enough.</p>"
                 "<ul class=plain>%s</ul></section>" % "".join(
                     "<li>%s <span class=paths>%s</span></li>" % (e(p.get("title")), e(p.get("example", "")))
                     for p in data["positives"]))
    if data.get("inventory"):
        rows = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % e(r.get(k, "")) for k in
                       ("data", "where", "category", "purpose", "third_parties")) for r in data["inventory"])
        h.append("<section><h2>Personal data inventory</h2><div class=scroll><table><thead><tr><th>Data<th>Where<th>Category"
                 "<th>Purpose<th>Shared with</thead>%s</table></div></section>" % rows)
    for key, title in (("cannot_verify", "Cannot verify from code"), ("amended_notes", "What the 2025 amendment changes"),
                       ("next_steps", "Next steps")):
        if data.get(key):
            h.append("<section><h2>%s</h2>%s</section>" % (title, list_html(data[key])))
    cov = data.get("coverage") or {}
    if cov:
        h.append("<section><h2>Coverage</h2><p>%s</p></section>" % e(
            "; ".join("%s: %s" % (k.replace("_", " "), v) for k, v in cov.items())))
    h.append("<footer>%s</footer><script>%s</script></main></body></html>" % (e(DISCLAIMER), JS))
    return "".join(h)


JS = """
(function(){
var box=document.getElementById('filters'),items=[].slice.call(document.querySelectorAll('.item'));
if(box&&items.length){
 var kinds=[['all','All'],['fail','Fails'],['partial','Partly meets'],['pass','Meets'],['review','Needs review']];
 kinds.forEach(function(k){
  var n=k[0]=='all'?items.length:items.filter(function(i){return i.dataset.status==k[0]}).length;
  if(!n)return;
  var b=document.createElement('button');b.type='button';b.textContent=k[1]+' ('+n+')';
  b.setAttribute('aria-pressed',k[0]=='all');b.dataset.k=k[0];box.appendChild(b);
 });
 box.addEventListener('click',function(ev){
  var b=ev.target.closest('button');if(!b)return;
  [].forEach.call(box.children,function(c){c.setAttribute('aria-pressed',c===b)});
  items.forEach(function(i){i.hidden=!(b.dataset.k=='all'||i.dataset.status==b.dataset.k)});
 });
}
window.addEventListener('beforeprint',function(){items.forEach(function(i){i.open=true})});
if(location.hash){var t=document.querySelector(location.hash);if(t&&t.tagName=='DETAILS')t.open=true}
window.addEventListener('hashchange',function(){var t=document.querySelector(location.hash);if(t&&t.tagName=='DETAILS')t.open=true});
})();
"""

CSS = """
:root{color-scheme:light dark;--paper:#F4F7F8;--ink:#142A33;--muted:#52666E;--rule:#CBD6DA;--accent:#1D4E89;
--fail:#B3261E;--partial:#8F5A00;--pass:#1F6B45;--review:#3A4FA3;
--serif:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
--sans:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;--mono:ui-monospace,SFMono-Regular,Menlo,monospace}
@media(prefers-color-scheme:dark){:root{--paper:#0F1C22;--ink:#E6EEF0;--muted:#9DB0B7;--rule:#2A3B43;--accent:#8DB6F0;
--fail:#FF8F85;--partial:#E5B454;--pass:#6FD39A;--review:#A5B4F5}}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 var(--sans)}
main{max-width:58rem;margin:0 auto;padding:2.5rem 1.25rem 4rem}
h1,h2,h3{font-family:var(--serif);font-weight:600;line-height:1.15;margin:0}
h1{font-size:1rem;font-family:var(--sans);font-weight:600;color:var(--muted)}
.project{font:600 2rem/1.15 var(--serif);margin:.15rem 0 1rem}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:.5rem 2rem;margin:0;font-size:.875rem}
.facts dt{color:var(--muted)}.facts dd{margin:0}
section{margin-top:2.75rem}
h2{font-size:1.5rem;margin-bottom:.75rem}
h3{font-size:1.1rem;margin:2rem 0 .5rem}h3 .n{font:400 .875rem var(--sans);color:var(--muted);margin-left:.4rem}
.verdict{margin-top:2rem;border-top:3px solid var(--ink);padding-top:1.25rem}
.verdict h2{font-size:clamp(2rem,6vw,3.25rem);margin-bottom:.6rem}
.lede{max-width:44rem;font-size:1.0625rem;margin:0 0 1.25rem}
.strip{display:flex;height:.875rem;gap:2px;transform-origin:left;animation:grow .7s ease-out both}
.strip i{display:block;min-width:.5rem}
.strip .fail{background:var(--fail)}.strip .partial{background:var(--partial)}
.strip .pass{background:var(--pass)}.strip .review{background:var(--review)}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.legend{display:flex;flex-wrap:wrap;gap:.25rem 1.25rem;list-style:none;margin:.6rem 0 0;padding:0;font-size:.875rem;font-weight:600}
.legend .fail{color:var(--fail)}.legend .partial{color:var(--partial)}.legend .pass{color:var(--pass)}.legend .review{color:var(--review)}
.score{margin:.6rem 0 0;font-size:.875rem;color:var(--muted)}
.first{margin:0;padding-left:1.4rem;max-width:44rem}.first li{padding:.15rem 0 .15rem .25rem}
a{color:var(--accent)}a:focus-visible,summary:focus-visible,button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.filters{display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:.5rem}
.filters button{font:inherit;font-size:.875rem;padding:.3rem .8rem;border:1px solid var(--rule);background:transparent;color:var(--ink);border-radius:2px;cursor:pointer}
.filters button[aria-pressed=true]{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.ledger{border-top:1px solid var(--rule)}
.item{border-bottom:1px solid var(--rule);padding-left:1.25rem;box-shadow:inset 3px 0 0 var(--muted)}
.item.fail{box-shadow:inset 8px 0 0 var(--fail)}.item.partial{box-shadow:inset 5px 0 0 var(--partial)}
.item.pass{box-shadow:inset 2px 0 0 var(--pass)}.item.review{box-shadow:inset 4px 0 0 var(--review)}
.item[hidden]{display:none}
summary{display:grid;grid-template-columns:7.5rem 1fr auto;gap:.25rem 1rem;align-items:baseline;padding:.8rem 0;cursor:pointer;list-style:none}
summary::-webkit-details-marker{display:none}
.st{font-weight:700;font-size:.875rem}
.fail>summary .st{color:var(--fail)}.partial>summary .st{color:var(--partial)}.pass>summary .st{color:var(--pass)}.review>summary .st{color:var(--review)}
.ttl{font-weight:600}
.side{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:0 .9rem;font-size:.8125rem;color:var(--muted)}.fid{font-family:var(--mono)}
.detail{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 2.5rem;padding:.25rem 0 1.1rem 8.75rem}
.detail:empty{display:none}
h4{font:700 .875rem var(--sans);margin:.9rem 0 .25rem}
.detail p,.detail ul{margin:0;max-width:34rem}.detail ul{padding-left:1.1rem}
.paths{font-family:var(--mono);font-size:.8125rem;word-break:break-all}
.item[open]>summary .ttl{text-decoration:underline;text-underline-offset:3px}
.plain{padding-left:1.1rem;margin:0}.note{color:var(--muted);margin:0 0 .5rem}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.875rem}
th{text-align:left;font-weight:700;border-bottom:2px solid var(--ink)}
th,td{padding:.45rem .75rem .45rem 0;vertical-align:top}td{border-bottom:1px solid var(--rule)}
footer{margin-top:3rem;padding-top:1rem;border-top:1px solid var(--rule);color:var(--muted);font-size:.8125rem;max-width:44rem}
@media(max-width:44rem){
 summary{grid-template-columns:1fr}.side{justify-content:flex-start}
 .detail{grid-template-columns:1fr;padding-left:0}
}
@media(prefers-reduced-motion:reduce){.strip{animation:none}}
@media print{body{background:#fff;color:#000}.filters{display:none}.item{break-inside:avoid}}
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
