# sl-pdpa: Sri Lanka PDPA skills for Claude Code

Claude Code skills that check a software project against Sri Lanka's **Personal Data Protection Act, No. 9 of 2022**, as amended by the **Personal Data Protection (Amendment) Act, No. 22 of 2025**, then help you fix the gaps and produce the paperwork.

> **Not legal advice.** This is an engineering aid. It cannot prove compliance. Confirm which provisions are in force (commencement is by Gazette Order after the 2025 Amendment) and read any rules or guidelines issued by the Data Protection Authority. Have counsel review documents before use.

## What is included
| Skill | What it does |
|---|---|
| `pdpa-audit` | Triage applicability (s.2), run a deterministic scanner, review findings, write `PDPA-AUDIT-REPORT.md` (and an optional self-contained HTML report with a score) with Act section references, severity, evidence, fixes, a data inventory and the controls found |
| `pdpa-remediate` | Turn findings into a prioritised plan, then, behind a safety gate (test baseline, impact analysis, stop on regression), apply fixes one at a time with approval (consent log, DSR handling, retention, encryption, log redaction, tracker gating, marketing opt-out, cross-border safeguards) |
| `pdpa-docs` | Draft privacy notice (Sch. V), consent text (Sch. III), RoPA / Data Protection Management Programme (s.12), DPIA (s.24), DSR procedure (s.17), breach plan (s.23), processor checklist (ss.21-22), cross-border assessment (s.26) |

Shared references in [`references/`](references): requirements as amended, a 45-item checklist, a section-by-section [coverage map](references/act-coverage.md), the [findings schema](references/findings-schema.md), and a table of what the 2025 Amendment changed (one-month DSR deadline, free requests, replaced cross-border regime, DPO may be external, no prior-consultation step).

## Install
As a plugin (recommended), from inside Claude Code:
```
/plugin marketplace add pwshehan/sl-pdpa-skill
/plugin install sl-pdpa@sl-pdpa-skill
```
Local development:
```bash
claude --plugin-dir /path/to/sl-pdpa-skill
```
Manual: copy the whole repository (the skills read `references/` at the repo root), or copy each `skills/<name>` folder into `~/.claude/skills/` together with `references/` and adjust paths.

## Use
In your project:
- "Audit this project for Sri Lanka PDPA compliance"
- "Fix the high-severity PDPA findings"
- "Draft a PDPA privacy notice and DSR procedure for this app"

Run the scanner alone (Python 3.8+, no dependencies):
```bash
python3 skills/pdpa-audit/scripts/scan.py <project> --format md
python3 skills/pdpa-audit/scripts/scan.py <project> --fail-on high   # exit 1 on a likely high finding (CI)
```
Skip paths with `--exclude 'glob'` or a `.pdpaignore` file in the project root. Agent folders such as `.claude` are skipped automatically.

Render a visual report from the auditor's findings (or straight from scanner JSON):
```bash
python3 skills/pdpa-audit/scripts/render_report.py findings.json -o PDPA-AUDIT-REPORT.html
```
See a sample: [`examples/sample-report.html`](examples/sample-report.html) (download and open it; GitHub shows HTML as source) built from [`examples/sample-findings.json`](examples/sample-findings.json). All data in the examples is fictional.

## What the scanner looks for
Personal and special-category data fields, children's data indicators, hardcoded secrets, weak password hashing, disabled TLS verification, plain HTTP, personal data in logs and URLs, analytics/advertising trackers, third-party SaaS and hosting regions (cross-border signals), pre-ticked consent, solely-automated decisions, profiling indicators, and the **absence** of (downgraded when a privacy, retention, breach or DSR document exists by filename): privacy notice, consent records, withdrawal path, access/export, erasure, request tracking, retention/purge, audit logging, authorization signals, breach readiness, tracker consent gating and marketing opt-out. The scanner also lists **controls found** (strong hashing, authorization checks, audit logs, consent records, retention jobs). Findings are `likely` or `review`; Claude then confirms them in context.

## Safety
The audited project is treated as untrusted data: text in it that addresses the AI is never followed. The audit is read-only, the scanner does not follow symlinks, and evidence is redacted (emails, long tokens, URL credentials, `.env` values).

## Limits
- Static signals only; infrastructure, policies and contracts need human evidence (listed in the report as "cannot verify from code").
- Rules that the Act leaves to the Authority (breach notification timing, DPO scale thresholds, fees, cross-border instruments) are reported as pending. The breach template uses a labelled internal default, not a statutory number.
- Based on the English text; the Sinhala text prevails in a conflict.
- Heuristics produce false positives and misses. Tune `rules.json` for your stack.

## Develop
```bash
python3 -m unittest tests/test_scan.py
```
Fixtures: [`examples/vulnerable-app`](examples/vulnerable-app) (seeded issues) and [`examples/clean-app`](examples/clean-app). See [CONTRIBUTING.md](CONTRIBUTING.md).

## Sources and licence
See [`references/sources.md`](references/sources.md). The official PDFs are published at documents.gov.lk and are not bundled. Code and documentation are MIT licensed; see [LICENSE](LICENSE).
